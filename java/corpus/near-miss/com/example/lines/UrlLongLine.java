// java-kind: library
// A library with long lines that the line-length rule lets through, each for a stated reason.

package com.example.lines;

import com.example.configuration.subsystems.defaults.registry.providers.shared.DefaultSettingsRegistryProvider;
import java.util.List;

/**
 * Prints help for a command.
 *
 * <p>The layout of the help text is described at
 * https://example.com/documentation/reference/command-line/help-text/formatting-rules/long-form-page-guide
 */
public final class UrlLongLine {

  // https://example.com/documentation/reference/command-line/help-text/formatting-rules/long-form-page-guide
  private static final String HELP =
      """
      Usage: tool [options] FILE
      The help text is printed when the tool is started without arguments, and it lists every option once.
      """;

  /**
   * Gives the help text.
   *
   * @return the text, ending with a line break
   */
  public static String getHelpText() {
    return HELP;
  }

  /**
   * Gives the help text as lines.
   *
   * @return the lines of the text
   */
  public static List<String> getHelpLines() {
    return HELP.lines().toList();
  }

  /**
   * Describes where the settings of a command come from.
   *
   * @param provider the provider of the settings
   * @return a short description
   */
  public static String describeProvider(DefaultSettingsRegistryProvider provider) {
    return "settings from " + provider;
  }
}
