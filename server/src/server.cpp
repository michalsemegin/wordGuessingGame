#include "../include/config.hpp"
#include "../include/server_handlers.hpp"
#include <arpa/inet.h>
#include <csignal>
#include <iostream>
#include <netinet/in.h>
#include <poll.h>
#include <unistd.h>

int main() {
  // Load configuration
  Config config;
  try {
    config = Config::load("config.json");
  } catch (const std::exception &e) {
    std::cerr << "Failed to load config: " << e.what() << std::endl;
    return 1;
  }

  // Ignore SIGPIPE - handle send errors gracefully instead
  signal(SIGPIPE, SIG_IGN);

  struct sockaddr_in address;

  // setup server socket
  int server_fd = setupServerSocket(config.server.port, address);
  if (server_fd < 0) {
    std::cerr << "Error setting up server socket" << std::endl;
    return 1;
  }

  std::cout << "Server started on port " << config.server.port << std::endl;

  // setup poll
  std::vector<struct pollfd> poll_fds;
  struct pollfd server_poll_fd;
  server_poll_fd.fd = server_fd;
  server_poll_fd.events = POLLIN;
  poll_fds.push_back(server_poll_fd);

  // setup game state
  GameState game(config.game.round_duration,
                 config.game.disconnected_player_timeout_seconds,
                 config.game.letter_generation.min_words_sample,
                 config.game.letter_generation.max_words_sample,
                 config.game.letter_generation.min_letters_count,
                 config.game.letter_generation.max_letters_count);
  if (!game.loadDictionary(config.game.dictionary_path)) {
    std::cerr << "Error loading dictionary" << std::endl;
    return 1;
  }

  std::cout << "Dictionary loaded" << std::endl;
  std::cout << "Waiting for players..." << std::endl;

  // main loop
  while (true) {
    int poll_count =
        poll(poll_fds.data(), poll_fds.size(), config.server.poll_timeout_ms);

    if (poll_count < 0) {
      perror("poll");
      break;
    }

    // check round status
    if (!game.isRoundActive()) {
      game.startNewRound();
      broadcastNewRound(game, poll_fds);
    }

    // process messages
    for (size_t i = 0; i < poll_fds.size(); i++) {
      // Check for disconnection (POLLHUP, POLLERR) or incoming data (POLLIN)
      if (poll_fds[i].revents & (POLLHUP | POLLERR)) {
        if (poll_fds[i].fd != server_fd) {
          std::cout << "Client disconnected (POLLHUP/POLLERR)" << std::endl;
          clientDisconnect(poll_fds[i].fd, i, game, poll_fds);
          i--; // re-process the current index
        }
        continue;
      }

      if (poll_fds[i].revents & POLLIN) {
        if (poll_fds[i].fd == server_fd) {
          newConnection(server_fd, address, poll_fds);
        } else {
          // messages from players
          std::vector<char> buffer(config.server.buffer_size);
          int client_fd = poll_fds[i].fd;
          int read_len =
              read(client_fd, buffer.data(), config.server.buffer_size);
          if (read_len <= 0) {
            clientDisconnect(client_fd, i, game, poll_fds);
            i--; // re-process the current index
            continue;
          } else {
            buffer[read_len] = '\0';
            std::string raw_msg(buffer.data());
            std::cout << "Received message: " << raw_msg << std::endl;

            try {
              json j = json::parse(raw_msg);
              std::string type = j.value("type", "");

              if (type == Protocol::MSG_NICK_REQUEST) {
                nickRequest(client_fd, j, game);
              } else if (type == Protocol::MSG_GAME_REQUEST) {
                gameRequest(client_fd, game);
              } else if (type == Protocol::MSG_NEW_WORD) {
                newWord(client_fd, j, game, poll_fds);
              } else if (type == Protocol::MSG_PING) {
                json pong;
                pong["type"] = "pong";
                sendJson(client_fd, pong);
              } else {
                std::cerr << "Unknown message type: " << type << std::endl;
              }
            } catch (json::parse_error &e) {
              std::cerr << "Error parsing JSON: " << e.what() << std::endl;
            }
          }
        }
      }
    }
  }

  return 0;
}
