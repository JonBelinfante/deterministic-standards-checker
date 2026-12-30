// java-kind: library
// A library with a method that throws IOException and has no tag for it in its Javadoc.

package com.example.doc;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;

/**
 * Measures text files.
 */
public final class Doc007MissingThrowsTag {

  /**
   * Counts the lines of a file.
   *
   * @param file the file to read
   * @return the number of lines
   */
  public static int countLines(Path file) throws IOException {
    return Files.readAllLines(file).size();
  }
}
