// java-kind: library

package com.example;

import java.io.Reader;
import java.io.StringReader;

public class TryWithResources {
    public void run(String text) {
        try (Reader reader = new StringReader(text)) {
            reader.read();
        } catch (Exception e) {
            System.err.println("not read");
        }
    }
}
