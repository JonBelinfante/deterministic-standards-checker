// java-kind: test
// Tests of KeyValueParser: good lines, comments and blank lines, and a line that is wrong.

package com.example.parsing;

import java.util.Map;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

final class KeyValueParserTest {

  private final KeyValueParser parser = new KeyValueParser();

  @Test
  void parseSettings_readsKeysAndValues() {
    Map<String, String> settings = parser.parseSettings("name = demo\nport=8080");
    assertEquals(Map.of("name", "demo", "port", "8080"), settings);
  }

  @Test
  void parseSettings_skipsCommentsAndBlankLines() {
    String text = """
        # the colour of the page

        colour=green
        """;
    assertEquals(Map.of("colour", "green"), parser.parseSettings(text));
  }

  @Test
  void parseSettings_rejectsALineWithoutASeparator() {
    assertThrows(IllegalArgumentException.class, () -> parser.parseSettings("just words"));
  }
}
