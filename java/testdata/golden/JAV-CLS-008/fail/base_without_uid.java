// java-kind: library

package com.example;

import java.io.Serializable;

public class BaseWithoutUid implements Serializable {
    static class Derived extends BaseWithoutUid {}
}
