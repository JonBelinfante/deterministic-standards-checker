// java-kind: library

package com.example;

import java.io.Closeable;
import java.io.IOException;

public class TwoCloseCalls {
    public void shut(Closeable first, Closeable second) {
        try {
            first.close();
            second.close();
        } catch (IOException e) {
        }
    }
}
