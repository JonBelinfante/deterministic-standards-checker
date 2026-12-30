// java-kind: application
// An application whose work is done by one long method.

package com.example.poor;

import java.util.List;

/**
 * Looks at the lines it is given and says what they mostly hold.
 */
public final class OneBigMethod {

  private OneBigMethod() {}

  /**
   * Prints what the arguments mostly hold.
   *
   * @param args the lines to look at
   */
  public static void main(String[] args) {
    System.out.println(describeLines(List.of(args)));
  }

  /**
   * Says what the lines mostly hold.
   *
   * @param lines the lines to look at
   * @return one word: empty, short, blank, numbers, words or mixed
   */
  static String describeLines(List<String> lines) {
    if (lines.isEmpty()) {
      return "empty";
    }

    // Find the longest line.
    int longest = 0;
    for (String line : lines) {
      if (line.length() > longest) {
        longest = line.length();
      }
    }
    if (longest == 1) {
      return "short";
    }

    // Count the blank lines, the numbers and the words.
    int blank = 0;
    int numbers = 0;
    int words = 0;
    for (String line : lines) {
      if (line.isBlank()) {
        blank++;
      } else {
        for (String token : line.split(" ")) {
          if (!token.isEmpty() && Character.isDigit(token.charAt(0))) {
            numbers++;
          } else {
            words++;
          }
        }
      }
    }

    // Choose the word that fits best.
    if (blank == lines.size()) {
      return "blank";
    }
    if (numbers > words) {
      return "numbers";
    }
    if (words > numbers) {
      return "words";
    }
    return "mixed";
  }
}
