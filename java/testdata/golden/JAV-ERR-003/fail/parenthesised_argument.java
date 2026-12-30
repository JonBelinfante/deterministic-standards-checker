// java-kind: library

package com.example;

public class ParenthesisedArgument {
    public void run(Exception e) {
        consume((e).printStackTrace());
    }

    private void consume(Object value) {
    }
}
