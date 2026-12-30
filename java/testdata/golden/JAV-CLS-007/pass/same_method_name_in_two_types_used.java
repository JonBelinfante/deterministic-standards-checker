// java-kind: library

package com.example;

public class SameMethodNameInTwoTypesUsed {
    private void reset() {}

    void run() {
        reset();
    }

    static class Inner {
        private void reset() {}

        void run() {
            reset();
        }
    }
}
