// java-kind: library

package com.example;

import java.io.Reader;

public class TwoCloseCalls {
    public void run(Reader first, Reader second) {
        try {
            first.close();
            second.close();
        } catch (Exception e) {
            System.err.println("not closed");
        }
    }
}
