// java-kind: library

package com.example;

import java.io.File;
import java.io.FileWriter;
import java.io.IOException;

public class FileWriterVariable {
    public FileWriter run(File file, boolean append) throws IOException {
        return new FileWriter(file, append);
    }
}
