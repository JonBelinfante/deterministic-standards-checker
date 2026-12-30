// java-kind: library
// A library with string concatenations in which only one literal ends in a newline.

package com.example.idioms;

/**
 * Formats short pieces of text.
 */
public final class NewlineStrings {

  /**
   * Formats a name and a count on two lines.
   *
   * @param name the name
   * @param count the count
   * @return the two lines
   */
  public String formatSummary(String name, int count) {
    return "Name: " + name + "\n" + "Count: " + count;
  }

  /**
   * Formats a warning that ends with a line end.
   *
   * @param message the warning
   * @return the text with its line end
   */
  public String formatWarning(String message) {
    return "warning: " + message + " (see the log)\n";
  }

  /**
   * Formats a title with a line under it.
   *
   * @param title the title
   * @return the title and an underline of the same length
   */
  public String formatTitle(String title) {
    return title + "\n" + "=".repeat(title.length());
  }
}
