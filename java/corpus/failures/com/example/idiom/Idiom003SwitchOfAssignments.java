// java-kind: library
// A library with an arrow switch statement whose arms all assign one variable.

package com.example.idiom;

/**
 * Describes ratings given by customers.
 */
public final class Idiom003SwitchOfAssignments {

  /**
   * Gives the word for a rating of stars.
   *
   * @param stars the number of stars
   * @return the word for the rating
   */
  public static String describeRating(int stars) {
    String label;
    switch (stars) {
      case 1 -> label = "poor";
      case 2 -> label = "fair";
      default -> label = "good";
    }
    return label;
  }
}
