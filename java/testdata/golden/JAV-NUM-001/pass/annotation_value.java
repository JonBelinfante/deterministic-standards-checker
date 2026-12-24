// java-kind: library

package com.example;

public class AnnotationValue {
    @Timeout(30)
    void run() {
    }

    void check(@Size(max = 40) String name) {
    }
}
