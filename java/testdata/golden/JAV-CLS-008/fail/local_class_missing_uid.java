// java-kind: library

package com.example;

import java.io.Serializable;

public class LocalClassMissingUid {
    void run() {
        class Local implements Serializable {}
    }
}
