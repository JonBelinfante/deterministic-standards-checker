// java-kind: library

package com.example;

public class QualifiedOperand {
    private Integer value;

    boolean same(QualifiedOperand other) {
        return other.value == value;
    }
}
