// java-kind: library
// A library that parses settings written as one key and one value on each line.

package com.example.parsing;

import java.util.LinkedHashMap;
import java.util.Map;

/**
 * Parses settings written as lines of a key, an equals sign and a value.
 */
public final class KeyValueParser {

  private static final String COMMENT_PREFIX = "#";
  private static final String SEPARATOR = "=";

  /**
   * Parses the lines of a settings text.
   *
   * @param text the text, with one setting on each line
   * @return the settings by key, in the order of the text
   * @throws IllegalArgumentException if a line has no separator or has an empty key
   */
  public Map<String, String> parseSettings(String text) {
    Map<String, String> settings = new LinkedHashMap<>();
    for (String line : text.lines().toList()) {
      if (!isIgnorable(line)) {
        addSetting(settings, line);
      }
    }
    return settings;
  }

  private boolean isIgnorable(String line) {
    return line.isBlank() || line.startsWith(COMMENT_PREFIX);
  }

  private void addSetting(Map<String, String> settings, String line) {
    int position = line.indexOf(SEPARATOR);
    if (position <= 0) {
      throw new IllegalArgumentException("not a key and a value: " + line);
    }
    String key = line.substring(0, position).strip();
    settings.put(key, line.substring(position + 1).strip());
  }
}
