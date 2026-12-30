// java-kind: library

package com.example;

public class SameNameTwoClasses {
    private int count = 0;

    public int count() {
        return count;
    }

    public static class Other {
        private int count;

        public void set(int value) {
            count = value;
        }
    }
}
