#ifndef CONFIG_HPP
#define CONFIG_HPP

#include <string>

struct ServerConfig {
  int port;
  int buffer_size;
  int poll_timeout_ms;
};

struct LetterGenerationConfig {
  int min_words_sample;
  int max_words_sample;
  int min_letters_count;
  int max_letters_count;
};

struct GameConfig {
  int round_duration;
  std::string dictionary_path;
  int disconnected_player_timeout_seconds;
  LetterGenerationConfig letter_generation;
};

struct Config {
  ServerConfig server;
  GameConfig game;

  // Load config from JSON file
  static Config load(const std::string &config_path = "config.json");
};

#endif // CONFIG_HPP
