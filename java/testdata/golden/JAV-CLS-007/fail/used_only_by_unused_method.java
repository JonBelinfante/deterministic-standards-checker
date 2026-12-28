// java-kind: library

package com.example;

public class UsedOnlyByUnusedMethod {
    private void outer() {
        inner();
    }

    private void inner() {}
}
