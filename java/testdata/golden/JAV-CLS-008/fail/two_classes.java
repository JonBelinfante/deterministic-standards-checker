// java-kind: library

package com.example;

import java.io.Serializable;

public class TwoClasses implements Serializable {
    static class Inner implements Serializable {
        private int size;
    }
}
