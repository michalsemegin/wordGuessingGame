#pragma once

#include <chrono>
#include <map>
#include <string>
#include <unordered_set>
#include <vector>

struct Player {
  std::string nick;
  int score = 0;
  std::chrono::steady_clock::time_point disconnect_time; // For cleanup
};

class GameState {
public:
  GameState(int round_duration, int disconnected_timeout,
            int min_words, int max_words, int min_letters, int max_letters);
  bool loadDictionary(const std::string &filepath);

  // game flow
  void startNewRound();
  bool isRoundActive() const;
  int getTimeLeft() const;

  // player menagement
  bool addPlayer(int socket_fd, const std::string &nick);
  void removePlayer(int socket_fd);
  std::string getPlayerNick(int socket_fd) const;

  // gameplay

  // returns: 0: correct, 1: not in dict, 2: already guessed, 3: invalid
  int processWordAttempt(int socket_fd, std::string word);

  std::vector<std::string> getCurrentLetters() const;
  std::vector<std::string> getGuessedWords() const;
  std::vector<std::pair<std::string, int>> getRanking() const; // top 10

private:
  // dict with words
  std::unordered_set<std::string> dictionary;

  // current round state
  std::vector<std::string> current_letters;
  std::unordered_set<std::string> guessed_words_in_round;
  std::chrono::steady_clock::time_point round_start_time;
  int round_duration_time;         // in seconds (loaded from config)
  int disconnected_player_timeout; // in seconds, 0 = never cleanup

  // letter generation parameters
  int min_words_sample;
  int max_words_sample;
  int min_letters_count;
  int max_letters_count;

  // player state
  std::map<int, Player> players; // socket -> player (active players)
  std::map<std::string, Player>
      disconnected_players; // nick -> player (for score persistence)

  // helpers
  void generateLetters();
  bool canFormWord(const std::string &word,
                   const std::vector<std::string> &letters) const;
  void updateRanking();
  void cleanupDisconnectedPlayers(); // Remove old disconnected players
};
