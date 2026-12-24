// java-kind: library

package com.example;

import java.io.IOException;

public class SpecificThrows {
    public SpecificThrows() throws IllegalStateException, RuntimeException {
    }

    public void read() throws IOException {
    }

    public void sleep() throws InterruptedException {
    }
}
