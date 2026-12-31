// java-kind: library

package com.example;

import java.io.Reader;

public class CloseInIf {
    public void run(Reader reader) {
        try {
            if (reader != null) {
                reader.close();
            }
        } catch (Exception e) {
            System.err.println("not closed");
        }
    }
}
