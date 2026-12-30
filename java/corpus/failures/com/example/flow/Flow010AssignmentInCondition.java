// java-kind: library
// A library with an assignment inside the condition of an if.

package com.example.flow;

/**
 * Reads the parts of a setting written as name=value.
 */
public final class Flow010AssignmentInCondition {

  /**
   * Reads the name of a setting.
   *
   * @param setting the setting, such as colour=green
   * @return the text before the equals sign, or the whole text if there is none
   */
  public static String readName(String setting) {
    int index;
    if ((index = setting.indexOf('=')) >= 0) {
      return setting.substring(0, index);
    }
    return setting;
  }
}
