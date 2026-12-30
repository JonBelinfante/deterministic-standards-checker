// java-kind: library

package com.example;

public class BoxedFields {
    private Long left;
    private Long right;

    boolean same() {
        return left == right;
    }
}
