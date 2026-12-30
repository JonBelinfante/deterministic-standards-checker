// java-kind: library
// A library with a method of complexity 9: eight if statements in a row.

package com.example.func;

/**
 * Scores the strength of passwords.
 */
public final class Func001TooComplex {

  private static final int MIN_LENGTH = 8;
  private static final int STRONG_LENGTH = 12;

  /**
   * Scores a password from 0 to 8, one point for each good habit.
   *
   * @param password the password
   * @return the score
   */
  public static int scorePassword(String password) {
    int score = 0;
    if (password.length() >= MIN_LENGTH) {
      score++;
    }
    if (password.length() >= STRONG_LENGTH) {
      score++;
    }
    if (password.chars().anyMatch(Character::isUpperCase)) {
      score++;
    }
    if (password.chars().anyMatch(Character::isLowerCase)) {
      score++;
    }
    if (password.chars().anyMatch(Character::isDigit)) {
      score++;
    }
    if (password.contains("!")) {
      score++;
    }
    if (!password.contains(" ")) {
      score++;
    }
    if (!password.equalsIgnoreCase("password")) {
      score++;
    }
    return score;
  }
}
