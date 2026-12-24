// java-kind: library

package com.example;

public class LambdaInConstructor {
    private int count = 0;

    public LambdaInConstructor() {
        Runnable reset = () -> count = 1;
        reset.run();
    }

    public int count() {
        return count;
    }
}
