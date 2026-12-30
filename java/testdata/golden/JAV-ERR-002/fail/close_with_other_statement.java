// java-kind: library

package com.example;

import java.io.Writer;

public class CloseWithOtherStatement {
    public void run(Writer writer) {
        try {
            writer.flush();
            writer.close();
        } catch (Exception e) {
            System.err.println("not closed");
        }
    }
}
