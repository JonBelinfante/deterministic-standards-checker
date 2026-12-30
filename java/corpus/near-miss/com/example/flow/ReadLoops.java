// java-kind: library
// A library with read loops: an assignment in parentheses, compared in the condition of a while.

package com.example.flow;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStream;

/**
 * Measures streams by reading them.
 */
public final class ReadLoops {

  private static final int BUFFER_SIZE = 8192;

  /**
   * Counts the lines that are not blank.
   *
   * @param reader the reader to read to its end
   * @return the number of lines with text
   * @throws IOException if the reader fails
   */
  public static int countTextLines(BufferedReader reader) throws IOException {
    int found = 0;
    String line;
    while ((line = reader.readLine()) != null) {
      if (!line.isBlank()) {
        found++;
      }
    }
    return found;
  }

  /**
   * Counts the bytes of a stream, and stops soon after a limit.
   *
   * @param input the stream to read
   * @param limit the number of bytes after which no more are read
   * @return the number of bytes read
   * @throws IOException if the stream fails
   */
  public static long countBytes(InputStream input, long limit) throws IOException {
    byte[] buffer = new byte[BUFFER_SIZE];
    long total = 0;
    int count;
    while ((count = input.read(buffer)) >= 0 && total < limit) {
      total += count;
    }
    return total;
  }
}
