// java-kind: library

package com.example;

public interface InterfaceMethodJudged {
    default int limit() {
        return 30;
    }
}
