// java-kind: library
// A library with else-if chains that are fine: braces on every body, and under the limit.

package com.example.flow;

/**
 * Describes commands and values.
 */
public final class ElseIfChains {

  /**
   * Describes a command.
   *
   * @param command start, stop or pause
   * @return what the command does
   */
  public String describeCommand(String command) {
    if (command.equals("start")) {
      return "begin the job";
    } else if (command.equals("stop")) {
      return "end the job";
    } else if (command.equals("pause")) {
      return "hold the job";
    }
    return "unknown command";
  }

  /**
   * Measures a value: the size of a number, or the length of a text.
   *
   * @param value an Integer or a String
   * @return the measure, or 0 for another type
   */
  public int measureValue(Object value) {
    if (value instanceof Integer number) {
      return number;
    } else if (value instanceof String text) {
      return text.length();
    }
    return 0;
  }
}
