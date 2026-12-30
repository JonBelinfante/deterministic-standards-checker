// java-kind: library
// A library with a method of complexity exactly 8, which the limit allows.

package com.example.methods;

import java.util.List;

/**
 * Scores parcels for the sorting depot.
 */
public final class ComplexityEight {

  private static final int HEAVY_GRAMS = 5000;
  private static final int LIGHT_GRAMS = 500;
  private static final String RESERVED_PREFIX = "x-";

  /**
   * Scores a parcel: a higher score goes to the front of the queue.
   *
   * @param zone the delivery zone, one of N, S or E
   * @param grams the weight of the parcel in grams
   * @param tags the labels stuck on the parcel
   * @return the score, from 0 upwards
   */
  public int scoreParcel(String zone, int grams, List<String> tags) {
    int score = switch (zone) {
      case "N", "S" -> 1;
      case "E" -> 2;
      default -> 0;
    };
    if (grams > HEAVY_GRAMS) {
      score += 1;
    }
    if (score > 0 && grams < LIGHT_GRAMS) {
      score += 1;
    }
    long flagged =
        tags.stream().filter(tag -> tag.isEmpty() || tag.startsWith(RESERVED_PREFIX)).count();
    return score + (int) flagged;
  }
}
