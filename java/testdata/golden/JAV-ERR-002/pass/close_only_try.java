// java-kind: library

package com.example;

import java.io.Reader;

public class CloseOnlyTry {
    private Reader reader;

    public void run(Reader other) {
        try {
            other.close();
        } catch (Exception e) {
            System.err.println("not closed");
        }
        try {
            this.reader.close();
        } catch (Throwable t) {
            // nothing is lost
        }
    }
}
