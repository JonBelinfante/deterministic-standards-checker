// java-kind: library

package com.example;

import java.io.File;
import java.io.FileWriter;
import java.io.IOException;

public class FileWriterAppendTrue {
    public FileWriter run(File file) throws IOException {
        return new FileWriter(file, true);
    }
}
