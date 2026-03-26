#ifndef PROTOCOL_HPP
#define PROTOCOL_HPP

#include "json.hpp"
#include <string>

using json = nlohmann::json;

namespace Protocol {

inline std::string createMessage(const std::string &type,
                                 const json &payload = json::object()) {
  json j;
  j["type"] = type;
  if (!payload.empty()) {
    j.merge_patch(payload);
    for (auto &item : payload.items()) {
      j[item.key()] = item.value();
    }
  }
  return j.dump();
}

const std::string MSG_NICK_REQUEST = "nick_request";
const std::string MSG_GAME_REQUEST = "game_request";
const std::string MSG_NEW_WORD = "new_word";
const std::string MSG_PING = "ping";

// Server Responses
const std::string MSG_NICK_RESPONSE = "nick_response";
const std::string MSG_REJECT_JOIN = "reject_join";
const std::string MSG_ALLOW_JOIN = "allow_join";
const std::string MSG_GAME_STATE = "game_state";
const std::string MSG_NEW_WORD_RESPONSE = "new_word_response";
const std::string MSG_RANKING_UPDATE = "ranking_update";
const std::string MSG_GUESSED_WORDS = "guessed_words";
const std::string MSG_NAURA = "naura";
const std::string MSG_PLAYER_LEFT = "player_left";
const std::string MSG_NEW_ROUND = "new_round";
const std::string MSG_ROUND_OVER = "round_over";

} // namespace Protocol

#endif // PROTOCOL_HPP