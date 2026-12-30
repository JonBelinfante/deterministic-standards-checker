// java-kind: library
// A library in a deep source root: the folders above the package folders are not judged.

package com.example.deep;

/**
 * Counts the parts of a slash-separated path.
 */
public final class DeepSourceRoot {

  private static final String SEPARATOR = "/";

  /**
   * Counts the parts of the path that are not empty.
   *
   * @param path a path such as {@code a/b//c}
   * @return the number of parts, so 3 for the example
   */
  public static int countSegments(String path) {
    int count = 0;
    for (String part : path.split(SEPARATOR)) {
      if (!part.isEmpty()) {
        count++;
      }
    }
    return count;
  }

  /**
   * Tells whether the path starts at the root.
   *
   * @param path the path to test
   * @return true if the path starts with a slash
   */
  public static boolean isAbsolute(String path) {
    return path.startsWith(SEPARATOR);
  }
}
