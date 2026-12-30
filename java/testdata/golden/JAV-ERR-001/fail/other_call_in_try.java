// java-kind: library

package com.example;

import java.io.IOException;
import java.io.Writer;

public class OtherCallInTry {
    public void push(Writer writer) {
        try {
            writer.flush();
        } catch (IOException e) {
        }
    }
}
