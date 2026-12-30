// java-kind: library

package com.example;

public class QualifiedObjectAndOverride extends Base {
    public boolean equals(java.lang.Object other) {
        return other == this;
    }

    @java.lang.Override
    void payload(String text) {
    }
}
