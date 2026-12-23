// java-kind: library

package com.example;

public class NestedLambdaBodyJudgedOnce {
    void run() {
        Runnable task = () -> {
            first(); second();
        };
    }
}
