// java-kind: library

package com.example;

public class AssignedInNestedClass {
    private int count = 0;

    public int count() {
        return count;
    }

    public static class Resetter {
        public void reset(AssignedInNestedClass owner) {
            owner.count = 0;
        }
    }
}
