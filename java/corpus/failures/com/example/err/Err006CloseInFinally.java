// java-kind: library
// A library that opens a reader before a try and closes it in finally.

package com.example.err;

import java.io.BufferedReader;
import java.io.FileReader;
import java.io.IOException;
import java.nio.charset.StandardCharsets;

/**
 * Reads the first line of files.
 */
public final class Err006CloseInFinally {

  /**
   * Reads the first line of a file.
   *
   * @param path the path of the file
   * @return the first line, or null if the file is empty
   * @throws IOException if the file cannot be read
   */
  public static String readFirstLine(String path) throws IOException {
    BufferedReader reader = new BufferedReader(new FileReader(path, StandardCharsets.UTF_8));
    try {
      return reader.readLine();
    } finally {
      reader.close();
    }
  }
}
