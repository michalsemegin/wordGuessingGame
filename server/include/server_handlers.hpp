#ifndef SERVER_HANDLERS_HPP
#define SERVER_HANDLERS_HPP

#include "game_state.hpp"
#include "protocol.hpp"
#include <netinet/in.h>
#include <poll.h>
#include <vector>

// socket setup
int setupServerSocket(int port, struct sockaddr_in &address);

// connection handling
void newConnection(int server_fd, struct sockaddr_in &address,
                   std::vector<struct pollfd> &poll_fds);

void clientDisconnect(int client_fd, size_t index, GameState &game,
                      std::vector<struct pollfd> &poll_fds);

// message handling
void nickRequest(int client_fd, const json &j, GameState &game);
void gameRequest(int client_fd, GameState &game);
void newWord(int client_fd, const json &j, GameState &game,
             std::vector<struct pollfd> &poll_fds);

// broadcast
void broadcastNewRound(const GameState &game,
                       std::vector<struct pollfd> &poll_fds);
void broadcastPlayerLeft(const std::string &nick, int exclude_fd,
                         std::vector<struct pollfd> &poll_fds);

// utils
void sendJson(int fd, const json &msg);
std::vector<json> buildRanking(const GameState &game);

#endif // SERVER_HANDLERS_HPP