// java-kind: library

package com.example;

public class LambdaParameters {
    void run() {
        Comparator<String> order = (first, second) -> 0;
    }
}
