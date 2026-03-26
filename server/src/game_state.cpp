#include "../include/game_state.hpp" // change to include game_state.hpp
#include <algorithm>
#include <cctype>
#include <fstream>
#include <iostream>
#include <random>
#include <unordered_map>

GameState::GameState(int round_duration, int disconnected_timeout,
                     int min_words, int max_words, int min_letters,
                     int max_letters)
    : round_duration_time(round_duration),
      disconnected_player_timeout(disconnected_timeout),
      min_words_sample(min_words), max_words_sample(max_words),
      min_letters_count(min_letters), max_letters_count(max_letters) {
  startNewRound();
}

bool GameState::loadDictionary(const std::string &filepath) {
  std::ifstream file(filepath);
  if (!file.is_open()) {
    std::cerr << "Failed to open dictionary: " << filepath << std::endl;
    return false;
  }

  std::string word;
  while (file >> word) {
    // convert to uppercase
    std::transform(word.begin(), word.end(), word.begin(), ::toupper);
    // insert word if it is at least 3 characters long
    if (word.length() >= 3) {
      dictionary.insert(word);
    }
  }
  std::cout << "Loaded " << dictionary.size() << " words into dictionary"
            << std::endl;
  return true;
}

void GameState::startNewRound() {
  generateLetters();
  guessed_words_in_round.clear();
  round_start_time = std::chrono::steady_clock::now();

  std::string lettrs_str;
  for (const auto &letter : current_letters) {
    lettrs_str += letter;
  }

  std::cout << "New round started with letters: " << lettrs_str << std::endl;
}

bool GameState::isRoundActive() const {
  auto now = std::chrono::steady_clock::now();
  return (now - round_start_time) < std::chrono::seconds(round_duration_time);
}

int GameState::getTimeLeft() const {
  auto now = std::chrono::steady_clock::now();
  auto elapsed =
      std::chrono::duration_cast<std::chrono::seconds>(now - round_start_time)
          .count();
  int left = round_duration_time - (int)elapsed;
  return (left < 0) ? 0 : left;
}

bool GameState::addPlayer(int socket_fd, const std::string &nick) {
  // Cleanup old disconnected players
  cleanupDisconnectedPlayers();

  // Check if nick is already taken by an active player
  for (const auto &pair : players) {
    if (pair.second.nick == nick)
      return false; // nick taken
  }

  Player p;
  p.nick = nick;

  // Check if player was previously disconnected - restore their score
  auto disconnected_it = disconnected_players.find(nick);
  if (disconnected_it != disconnected_players.end()) {
    p.score = disconnected_it->second.score;
    std::cout << "Restoring player '" << nick << "' with " << p.score
              << " points" << std::endl;
    disconnected_players.erase(disconnected_it);
  }

  players[socket_fd] = p;
  return true;
}

void GameState::removePlayer(int socket_fd) {
  auto player_it = players.find(socket_fd);
  if (player_it != players.end()) {
    // Save player data for score persistence
    Player player = player_it->second;
    player.disconnect_time = std::chrono::steady_clock::now();
    disconnected_players[player.nick] = player;
    std::cout << "Saved player '" << player.nick << "' with " << player.score
              << " points" << std::endl;

    // Remove from active players
    players.erase(player_it);
  }
}

std::string GameState::getPlayerNick(int socket_fd) const {
  auto player = players.find(socket_fd);
  if (player != players.end())
    return player->second.nick;
  return "";
}

int GameState::processWordAttempt(int socket_fd, std::string word) {
  std::transform(word.begin(), word.end(), word.begin(), ::toupper);

  // not in dict
  if (dictionary.find(word) == dictionary.end())
    return 1;
  // already guessed
  if (guessed_words_in_round.count(word))
    return 2;
  // cannot form word
  if (!canFormWord(word, current_letters))
    return 3;

  // success
  guessed_words_in_round.insert(word);

  // add points
  int points = word.length();
  players[socket_fd].score += points;

  return 0;
}

std::vector<std::string> GameState::getCurrentLetters() const {
  return current_letters;
}

std::vector<std::string> GameState::getGuessedWords() const {
  return std::vector<std::string>(guessed_words_in_round.begin(),
                                  guessed_words_in_round.end());
}

std::vector<std::pair<std::string, int>> GameState::getRanking() const {
  std::vector<std::pair<std::string, int>> rank;
  for (const auto &pair : players) {
    rank.push_back({pair.second.nick, pair.second.score});
  }

  // sort desc by score
  std::sort(rank.begin(), rank.end(),
            [](const auto &a, const auto &b) { return a.second > b.second; });

  // top 10
  if (rank.size() > 10)
    rank.resize(10);

  return rank;
}

bool GameState::canFormWord(const std::string &word,
                            const std::vector<std::string> &letters) const {
  std::unordered_map<std::string, int> available_letters;
  for (const auto &letter : letters) {
    available_letters[letter]++;
  }

  for (size_t i = 0; i < word.length();) {
    unsigned char c = word[i];
    int char_len = 0;
    // 1 byte (ascii)
    if (c < 0x80)
      char_len = 1;
    // 2 bytes (polish letters)
    else if ((c & 0xE0) == 0xC0)
      char_len = 2;
    else {
      i++;
      continue;
    }

    if (i + char_len <= word.length()) {
      std::string letter = word.substr(i, char_len);
      if (available_letters[letter] > 0) {
        available_letters[letter]--;
      } else {
        return false;
      }
      i += char_len;
    } else {
      return false;
    }
  }
  return true;
}

void GameState::generateLetters() {
  current_letters.clear();

  static std::vector<std::string> all_words;
  if (all_words.empty()) {
    for (const auto &w : dictionary) {
      all_words.push_back(w);
    }
  }

  if (all_words.empty()) {
    current_letters = {"A", "L", "A", "M", "A", "K", "O", "T", "A"};
    return;
  }

  std::random_device rd;
  std::mt19937 g(rd());

  // 1. draw X words (from config)
  std::uniform_int_distribution<> dis_words_count(min_words_sample,
                                                  max_words_sample);
  int X = dis_words_count(g);

  std::vector<std::string> sampled_words = all_words;
  std::shuffle(sampled_words.begin(), sampled_words.end(), g);
  if ((int)sampled_words.size() > X) {
    sampled_words.resize(X);
  }

  // 2. build histogram
  std::map<std::string, int> histogram;
  for (const auto &w : sampled_words) {
    for (size_t i = 0; i < w.length();) {
      unsigned char c = w[i];
      int char_len = 0;
      // 1 byte (ascii)
      if (c < 0x80)
        char_len = 1;
      // 2 bytes (polish letters)
      else if ((c & 0xE0) == 0xC0)
        char_len = 2;
      else {
        i++;
        continue;
      }

      if (i + char_len <= w.length()) {
        std::string letter = w.substr(i, char_len);
        histogram[letter]++;
        i += char_len;
      } else {
        break;
      }
    }
  }

  // 3. build letters
  std::vector<std::string> pool;
  for (const auto &p : histogram) {
    for (int i = 0; i < p.second; i++) {
      pool.push_back(p.first);
    }
  }

  // 4. draw N letters (from config)
  std::uniform_int_distribution<> dis_letters_count(min_letters_count,
                                                    max_letters_count);
  int N = dis_letters_count(g);

  if ((int)pool.size() < N) {
    current_letters = pool;
  } else {
    current_letters = pool;
    std::shuffle(current_letters.begin(), current_letters.end(), g);
    current_letters.resize(N);
  }
}

void GameState::cleanupDisconnectedPlayers() {
  // If timeout is 0, never cleanup
  if (disconnected_player_timeout == 0) {
    return;
  }

  auto now = std::chrono::steady_clock::now();
  auto it = disconnected_players.begin();

  while (it != disconnected_players.end()) {
    // Remove players disconnected for longer than timeout
    auto elapsed = std::chrono::duration_cast<std::chrono::seconds>(
                       now - it->second.disconnect_time)
                       .count();

    if (elapsed > disconnected_player_timeout) {
      std::cout << "Cleaning up old player data: " << it->first << std::endl;
      it = disconnected_players.erase(it);
    } else {
      ++it;
    }
  }
}
