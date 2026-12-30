// java-kind: library

package com.example;

import java.io.Serializable;

public class SupertypeOnly {
    static class Base implements Serializable {
        private static final long serialVersionUID = 1L;
    }

    interface Marker extends Serializable {}

    static class Derived extends Base {}

    static class Tagged implements Marker {}
}
