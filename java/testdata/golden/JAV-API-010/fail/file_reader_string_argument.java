// java-kind: library

package com.example;

import java.io.FileReader;
import java.io.IOException;

public class FileReaderStringArgument {
    public FileReader run(String name) throws IOException {
        return new FileReader(name);
    }
}
