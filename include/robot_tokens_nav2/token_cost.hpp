// Header-only token cost helpers for a Nav2 costmap layer.
// No ROS or Nav2 headers are required; compile this in ordinary C++17.
// Copyright (c) 2026 Joshua Almeida
// SPDX-License-Identifier: MIT

#pragma once

#include <algorithm>
#include <cmath>
#include <stdexcept>

namespace robot_tokens_nav2 {

inline double tokens_for_distance(double tokens_per_meter, double meters) {
  if (tokens_per_meter < 0.0 || meters < 0.0) {
    throw std::invalid_argument("tokens_per_meter and meters must be >= 0");
  }
  return tokens_per_meter * meters;
}

inline double tokens_for_cells(double tokens_per_meter, double cell_size_m, int cell_count) {
  if (cell_count < 0) {
    throw std::invalid_argument("cell_count must be >= 0");
  }
  if (cell_size_m < 0.0) {
    throw std::invalid_argument("cell_size_m must be >= 0");
  }
  return tokens_for_distance(tokens_per_meter, cell_size_m * static_cast<double>(cell_count));
}

// Add token cost to a cell. tokens_per_cost is how many tokens map to +1 cost.
// The result is clamped to [0, max_cost] (Nav2 uses 0-255).
inline int inflate_cell(int base_cost, double added_tokens, double tokens_per_cost, int max_cost = 255) {
  if (base_cost < 0 || max_cost < 0) {
    throw std::invalid_argument("base_cost and max_cost must be >= 0");
  }
  if (added_tokens < 0.0 || tokens_per_cost < 0.0) {
    throw std::invalid_argument("added_tokens and tokens_per_cost must be >= 0");
  }
  int added = 0;
  if (tokens_per_cost > 0.0 && added_tokens > 0.0) {
    added = static_cast<int>(std::ceil(added_tokens / tokens_per_cost));
  }
  long value = static_cast<long>(base_cost) + static_cast<long>(added);
  if (value > static_cast<long>(max_cost)) {
    return max_cost;
  }
  return static_cast<int>(value);
}

}  // namespace robot_tokens_nav2
