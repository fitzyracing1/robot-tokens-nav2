// Copyright (c) 2026 Joshua Almeida
// SPDX-License-Identifier: MIT

#include "robot_tokens_nav2/token_cost.hpp"

#include <cmath>
#include <cstdlib>
#include <iostream>

static int failures = 0;

#define CHECK(cond)                                                             \
  do {                                                                          \
    if (!(cond)) {                                                              \
      std::cerr << "CHECK failed at " << __FILE__ << ":" << __LINE__ << " : "   \
                << #cond << std::endl;                                          \
      failures += 1;                                                            \
    }                                                                           \
  } while (0)

int main() {
  CHECK(robot_tokens_nav2::tokens_for_distance(2.0, 3.0) == 6.0);
  CHECK(robot_tokens_nav2::tokens_for_cells(2.0, 0.05, 10) == 1.0);
  CHECK(robot_tokens_nav2::inflate_cell(10, 2.0, 1.0) == 12);
  CHECK(robot_tokens_nav2::inflate_cell(250, 20.0, 1.0) == 255);
  CHECK(robot_tokens_nav2::inflate_cell(5, 0.1, 1.0) == 6);  // ceil
  CHECK(robot_tokens_nav2::inflate_cell(5, 0.0, 1.0) == 5);

  bool threw = false;
  try {
    robot_tokens_nav2::tokens_for_distance(-1.0, 1.0);
  } catch (const std::invalid_argument&) {
    threw = true;
  }
  CHECK(threw);

  if (failures != 0) {
    std::cerr << failures << " checks failed" << std::endl;
    return 1;
  }
  std::cout << "test_token_cost: ok" << std::endl;
  return 0;
}
