// java-kind: library

package com.example;

import java.io.Reader;

public class CloseInCatchBody {
    public void run(Reader reader) {
        try {
            reader.read();
        } catch (Exception e) {
            reader.close();
        }
    }
}
