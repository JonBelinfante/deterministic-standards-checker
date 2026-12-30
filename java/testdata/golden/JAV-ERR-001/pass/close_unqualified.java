// java-kind: library

package com.example;

public class CloseUnqualified {
    public void shut() {
        try {
            close();
        } catch (IllegalStateException e) {
        }
    }

    private void close() {
    }
}
