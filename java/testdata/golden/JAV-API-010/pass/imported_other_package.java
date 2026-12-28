// java-kind: library

package com.example;

import com.example.io.FileWriter;
import java.io.File;

public class ImportedOtherPackage {
    public FileWriter run(File file) {
        return new FileWriter(file);
    }
}
