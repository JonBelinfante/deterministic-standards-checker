// java-kind: library

package com.example;

public class SameFieldNameInTwoTypesUsed {
    private int count;

    int total() {
        return count;
    }

    static class Inner {
        private int count;

        int total() {
            return count;
        }
    }
}
