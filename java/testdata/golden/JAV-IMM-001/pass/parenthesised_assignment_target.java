// java-kind: library

package com.example;

public class ParenthesisedAssignmentTarget {
    private int count = 0;

    public void reset() {
        (count) = 1;
    }

    public int count() {
        return count;
    }
}
