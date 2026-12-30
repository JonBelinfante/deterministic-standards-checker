// java-kind: library

package com.example;

import java.io.FileReader;
import java.io.IOException;

public class AssignmentNotNew {
    public void run(FileReader source) throws IOException {
        FileReader reader = source;
        int count = 0;
        count = 5;
        reader = null;
        try {
            count = reader.read();
        } finally {
            reader.close();
        }
    }
}
