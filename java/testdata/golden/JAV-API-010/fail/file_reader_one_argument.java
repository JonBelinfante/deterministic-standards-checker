// java-kind: library

package com.example;

import java.io.File;
import java.io.FileReader;
import java.io.IOException;

public class FileReaderOneArgument {
    public FileReader run(File file) throws IOException {
        return new FileReader(file);
    }
}
