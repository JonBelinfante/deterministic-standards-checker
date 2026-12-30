// java-kind: library

package com.example;

import java.io.FileReader;
import java.io.FileWriter;
import java.io.IOException;

public class OnlyClosedVariableJudged {
    public void run(String from, String to) throws IOException {
        FileReader reader = new FileReader(from);
        FileWriter writer = new FileWriter(to);
        try {
            writer.write(reader.read());
        } finally {
            reader.close();
        }
    }
}
