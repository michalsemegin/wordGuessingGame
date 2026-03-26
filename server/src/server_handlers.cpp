#include "../include/server_handlers.hpp"
#include <arpa/inet.h>
#include <cstring>
#include <iostream>
#include <netinet/in.h>
#include <sys/socket.h>
#include <unistd.h>

#define BACKLOG 10

int setupServerSocket(int port, struct sockaddr_in &address) {
  int server_fd = socket(AF_INET, SOCK_STREAM, 0);
  if (server_fd == -1) {
    std::cerr << "Error creating socket" << std::endl;
    return -1;
  }

  int opt = 1;
  if (setsockopt(server_fd, SOL_SOCKET, SO_REUSEADDR, &opt, sizeof(opt)) < 0) {
    std::cerr << "Error setting SO_REUSEADDR" << std::endl;
    close(server_fd);
    return -1;
  }
  if (setsockopt(server_fd, SOL_SOCKET, SO_REUSEPORT, &opt, sizeof(opt)) < 0) {
    std::cerr << "Error setting SO_REUSEPORT" << std::endl;
    close(server_fd);
    return -1;
  }

  address.sin_family = AF_INET;
  address.sin_addr.s_addr = INADDR_ANY;
  address.sin_port = htons(port);

  if (bind(server_fd, (struct sockaddr *)&address, sizeof(address)) < 0) {
    std::cerr << "Error binding socket" << std::endl;
    close(server_fd);
    return -1;
  }

  if (listen(server_fd, BACKLOG) < 0) {
    std::cerr << "Error listening on socket" << std::endl;
    close(server_fd);
    return -1;
  }

  return server_fd;
}

void newConnection(int server_fd, struct sockaddr_in &address,
                   std::vector<struct pollfd> &poll_fds) {
  socklen_t addr_len = sizeof(address);
  int new_sock = accept(server_fd, (struct sockaddr *)&address, &addr_len);
  if (new_sock < 0) {
    std::cerr << "Error accepting connection" << std::endl;
    return;
  }

  std::cout << "New connection from " << inet_ntoa(address.sin_addr)
            << std::endl;

  struct pollfd client_poll_fd;
  client_poll_fd.fd = new_sock;
  client_poll_fd.events = POLLIN;
  poll_fds.push_back(client_poll_fd);
}

void clientDisconnect(int client_fd, size_t index, GameState &game,
                      std::vector<struct pollfd> &poll_fds) {
  std::string nick = game.getPlayerNick(client_fd);

  if (!nick.empty()) {
    broadcastPlayerLeft(nick, client_fd, poll_fds);
  }

  game.removePlayer(client_fd);
  close(client_fd);

  poll_fds[index] = poll_fds.back();
  poll_fds.pop_back();
}

void nickRequest(int client_fd, const json &j, GameState &game) {
  std::string nick = j.value("nick", "");
  json res;
  res["type"] = Protocol::MSG_NICK_RESPONSE;

  if (game.addPlayer(client_fd, nick)) {
    res["response"] = "free";
  } else {
    res["response"] = "taken";
  }

  sendJson(client_fd, res);
}

void gameRequest(int client_fd, GameState &game) {
  // Block joining when less than 60 seconds left in round
  if (game.getTimeLeft() < 60) {
    json reject;
    reject["type"] = Protocol::MSG_REJECT_JOIN;
    reject["reason"] = "round_ending";
    reject["time_left"] = game.getTimeLeft();
    sendJson(client_fd, reject);
    return;
  }

  json allow;
  allow["type"] = Protocol::MSG_ALLOW_JOIN;
  sendJson(client_fd, allow);

  // send current game state
  json state;
  state["type"] = Protocol::MSG_GAME_STATE;
  state["letters"] = game.getCurrentLetters();
  state["time_left"] = game.getTimeLeft();
  state["guessed_words"] = game.getGuessedWords();
  state["ranking"] = buildRanking(game);

  sendJson(client_fd, state);
}

void newWord(int client_fd, const json &j, GameState &game,
             std::vector<struct pollfd> &poll_fds) {
  // Reject words if round is not active
  if (!game.isRoundActive()) {
    json res;
    res["type"] = Protocol::MSG_NEW_WORD_RESPONSE;
    res["response"] = "round_not_active";
    sendJson(client_fd, res);
    return;
  }

  std::string word = j.value("word", "");
  int result = game.processWordAttempt(client_fd, word);

  json res;
  res["type"] = Protocol::MSG_NEW_WORD_RESPONSE;

  switch (result) {
  case 0:
    res["response"] = "correct_word";
    break;
  case 1:
    res["response"] = "wrong_word";
    break;
  case 2:
    res["response"] = "word_taken";
    break;
  case 3:
    res["response"] = "wrong_word";
    break;
  }

  sendJson(client_fd, res);

  if (result == 0) {
    json gw;
    gw["type"] = Protocol::MSG_GUESSED_WORDS;
    gw["guessed_words"] = game.getGuessedWords();
    std::string gw_msg = gw.dump();

    json ru;
    ru["type"] = Protocol::MSG_RANKING_UPDATE;
    ru["ranking"] = buildRanking(game);
    std::string ru_msg = ru.dump();

    for (size_t i = 1; i < poll_fds.size(); i++) {
      send(poll_fds[i].fd, gw_msg.c_str(), gw_msg.length(), MSG_NOSIGNAL);
      send(poll_fds[i].fd, ru_msg.c_str(), ru_msg.length(), MSG_NOSIGNAL);
    }
  }
}

void broadcastNewRound(const GameState &game,
                       std::vector<struct pollfd> &poll_fds) {
  json payload;
  payload["type"] = Protocol::MSG_NEW_ROUND;
  payload["letters"] = game.getCurrentLetters();
  payload["time_left"] = game.getTimeLeft();

  std::string msg = payload.dump();

  for (size_t i = 1; i < poll_fds.size(); i++) {
    ssize_t sent =
        send(poll_fds[i].fd, msg.c_str(), msg.length(), MSG_NOSIGNAL);
    if (sent < 0) {
      // Client disconnected, will be cleaned up in next poll iteration
      continue;
    }
  }
}

void broadcastPlayerLeft(const std::string &nick, int exclude_fd,
                         std::vector<struct pollfd> &poll_fds) {
  json payload;
  payload["type"] = Protocol::MSG_PLAYER_LEFT;
  payload["nick"] = nick;

  std::string msg = payload.dump();

  for (size_t i = 1; i < poll_fds.size(); i++) {
    if (poll_fds[i].fd != exclude_fd) {
      ssize_t sent =
          send(poll_fds[i].fd, msg.c_str(), msg.length(), MSG_NOSIGNAL);
      if (sent < 0) {
        // Client disconnected, will be cleaned up in next poll iteration
        continue;
      }
    }
  }
}

void sendJson(int fd, const json &msg) {
  std::string msg_str = msg.dump();
  send(fd, msg_str.c_str(), msg_str.length(), MSG_NOSIGNAL);
}

std::vector<json> buildRanking(const GameState &game) {
  auto ranking_list = game.getRanking();
  std::vector<json> ranking_json;

  for (const auto &p : ranking_list) {
    ranking_json.push_back({{"nick", p.first}, {"score", p.second}});
  }

  return ranking_json;
}