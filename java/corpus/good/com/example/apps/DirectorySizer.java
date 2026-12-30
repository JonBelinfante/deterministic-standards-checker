// java-kind: application
// An application that prints the total size of the regular files under a directory.

package com.example.apps;

import java.io.IOException;
import java.io.UncheckedIOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.stream.Stream;

/**
 * Adds up the sizes of the files below a directory.
 */
public final class DirectorySizer {

  private static final int EXIT_USAGE = 2;
  private static final int EXIT_UNREADABLE = 1;

  /**
   * Prints the number of bytes held by the regular files under the first argument.
   *
   * @param args one argument: the path of a directory
   */
  public static void main(String[] args) {
    if (args.length != 1) {
      System.err.println("usage: DirectorySizer DIRECTORY");
      System.exit(EXIT_USAGE);
    }
    try {
      System.out.println(calculateSize(Path.of(args[0])));
    } catch (IOException e) {
      System.err.println("cannot read " + args[0] + ": " + e.getMessage());
      System.exit(EXIT_UNREADABLE);
    }
  }

  private static long calculateSize(Path root) throws IOException {
    try (Stream<Path> paths = Files.walk(root)) {
      return paths.filter(Files::isRegularFile).mapToLong(DirectorySizer::readSize).sum();
    }
  }

  private static long readSize(Path file) {
    try {
      return Files.size(file);
    } catch (IOException e) {
      throw new UncheckedIOException(file.toString(), e);
    }
  }
}
