#include "../include/config.hpp"
#include "../include/json.hpp"
#include <fstream>
#include <iostream>
#include <stdexcept>

using json = nlohmann::json;

Config Config::load(const std::string &config_path) {
  std::ifstream config_file(config_path);

  if (!config_file.is_open()) {
    throw std::runtime_error("Failed to open config file: " + config_path);
  }

  json j;
  try {
    config_file >> j;
  } catch (const json::parse_error &e) {
    throw std::runtime_error("Failed to parse config file: " + std::string(e.what()));
  }

  Config config;

  // Load server config
  config.server.port = j["server"]["port"].get<int>();
  config.server.buffer_size = j["server"]["buffer_size"].get<int>();
  config.server.poll_timeout_ms = j["server"]["poll_timeout_ms"].get<int>();

  // Load game config
  config.game.round_duration = j["game"]["round_duration"].get<int>();
  config.game.dictionary_path = j["game"]["dictionary_path"].get<std::string>();
  config.game.disconnected_player_timeout_seconds = j["game"]["disconnected_player_timeout_seconds"].get<int>();

  // Load letter generation config
  config.game.letter_generation.min_words_sample = j["game"]["letter_generation"]["min_words_sample"].get<int>();
  config.game.letter_generation.max_words_sample = j["game"]["letter_generation"]["max_words_sample"].get<int>();
  config.game.letter_generation.min_letters_count = j["game"]["letter_generation"]["min_letters_count"].get<int>();
  config.game.letter_generation.max_letters_count = j["game"]["letter_generation"]["max_letters_count"].get<int>();

  std::cout << "Configuration loaded successfully from " << config_path << std::endl;
  std::cout << "  Server port: " << config.server.port << std::endl;
  std::cout << "  Round duration: " << config.game.round_duration << "s" << std::endl;
  if (config.game.disconnected_player_timeout_seconds == 0) {
    std::cout << "  Disconnected player timeout: disabled (never cleanup)" << std::endl;
  } else {
    std::cout << "  Disconnected player timeout: " << config.game.disconnected_player_timeout_seconds << "s" << std::endl;
  }

  return config;
}
