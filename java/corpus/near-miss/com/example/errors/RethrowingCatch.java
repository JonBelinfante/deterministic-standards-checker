// java-kind: library
// A library with catch clauses that are fine: a rethrow with the cause, and a close that fails.

package com.example.errors;

import java.io.IOException;
import java.io.Reader;
import java.nio.file.Files;
import java.nio.file.Path;

/**
 * Reads files and closes readers.
 */
public final class RethrowingCatch {

  /**
   * Reads the first line of a file.
   *
   * @param path the file
   * @return the first line
   */
  public String readFirstLine(Path path) {
    try {
      return Files.readAllLines(path).get(0);
    } catch (Exception e) {
      throw new IllegalStateException("cannot read " + path, e);
    }
  }

  /**
   * Gives the size of a file.
   *
   * @param path the file
   * @return the size in bytes
   */
  public long measureFile(Path path) {
    try {
      return Files.size(path);
    } catch (IOException e) {
      throw new RuntimeException("cannot measure " + path, e);
    }
  }

  /**
   * Closes a reader, and ignores a failure to close it.
   *
   * @param reader the reader to close
   */
  public void closeReader(Reader reader) {
    try {
      reader.close();
    } catch (IOException e) {
      // The reader is finished with, so a failure to close it changes nothing.
    }
  }
}
