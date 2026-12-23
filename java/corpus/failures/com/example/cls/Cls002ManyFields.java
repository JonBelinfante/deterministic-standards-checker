// java-kind: library
// A library with a class that holds 11 instance fields.

package com.example.cls;

/**
 * The settings of a printed report, with their defaults.
 */
public final class Cls002ManyFields {

  private final String paper = "A4";
  private final String orientation = "portrait";
  private final String margin = "narrow";
  private final String font = "serif";
  private final String colour = "black";
  private final String header = "none";
  private final String footer = "page number";
  private final String language = "en";
  private final String title = "Report";
  private final String author = "unknown";
  private final String encoding = "UTF-8";

  /**
   * Lists every setting on one line.
   *
   * @return the settings, separated by commas
   */
  public String describeSettings() {
    return String.join(
        ", ", paper, orientation, margin, font, colour, header, footer, language, title, author,
        encoding);
  }
}
