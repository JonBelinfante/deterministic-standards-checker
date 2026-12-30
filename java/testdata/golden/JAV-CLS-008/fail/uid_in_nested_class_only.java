// java-kind: library

package com.example;

import java.io.Serializable;

public class UidInNestedClassOnly implements Serializable {
    static class Inner {
        private static final long serialVersionUID = 1L;
    }
}
