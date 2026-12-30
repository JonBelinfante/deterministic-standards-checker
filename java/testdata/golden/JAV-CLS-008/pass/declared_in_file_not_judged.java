// java-kind: library

package com.example;

public class DeclaredInFileNotJudged {
    interface Serializable {}

    static class Inner implements Serializable {
        private int size;
    }
}
