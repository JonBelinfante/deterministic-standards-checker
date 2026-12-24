// java-kind: library

package com.example;

import java.io.FileWriter;
import java.io.IOException;

public class FinallyFlushOnly {
    public void run(String name) throws IOException {
        FileWriter out = new FileWriter(name);
        try {
            out.write("text");
        } finally {
            out.flush();
        }
    }
}
