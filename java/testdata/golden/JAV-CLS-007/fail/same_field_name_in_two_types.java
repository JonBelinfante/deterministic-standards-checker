// java-kind: library

package com.example;

public class SameFieldNameInTwoTypes {
    private int count;

    static class Inner {
        private int count;
    }
}
