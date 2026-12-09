"""Etrian Odyssey HD - Auto-Battle targeting mod
  weakest  (default): everyone focuses the enemy with the lowest  HP x Defense x (100 / R),  where R is
                      its best physical resistance (lowest of slash/thrust/shock, as a damage % ; 100 =
                      none; weaknesses are ignored; floored at 10). Ties go to the leftmost enemy.
  leftmost          : everyone focuses the leftmost living enemy.

Usage:  python eo_autobattle_patch.py GameAssembly.dll [weakest|leftmost]
        python eo_autobattle_patch.py GameAssembly.dll --revert
Works on the original DLL or one patched by eo_bag_patch.py (they do not overlap).
Re-run with the other mode to switch."""
import sys, shutil, os
CAVE_OFF = 0x193eee0
CAVE_LEN = 396
ORIG    = bytes.fromhex("48895c240848896c241048897424205741544155415641574883ec50803ddd775c0100418bf0488bfa448be10f85af000000488d0de7ec4801e8a2bf79fe488d0da3ee4801e896bf79fe488d0d77e74801e88abf79fe488d0dbb4b4901e87ebf79fe488d0d37124a01e872bf79fe488d0dc37b4c01e866bf79fe488d0d2f6e4a01e85abf79fe488d0d8be44a01e84ebf79fe488d0d0f5d4b01e842bf79fe488d0d6bab4901e836bf79fe488d0def5e4901e82abf79fe488d0d137d4b01e81ebf79fe488d0d3f404b01e812bf79fe488d0d634e4a01e806bf79fec6051f775c010133c9b301e896844aff488b0dd7e648014889442440f6813301000002740e83b9e0000000007505e8d3d571fe33c9e8fcd95a00803ddb075c010048894424387512488d0d9fe64801e8b2be79fe881dc2075c01488b058de64801f6803301000002741883b8e000000000750f488bc8e88bd571fe488b056ce64801488b80b800000033d28b4810e8d35dbb00488b0dc47a4c01bac7ffffff4889442430e85dba79fe488b0dae7a4c01bac4")
LEFTMOST= bytes.fromhex("53565741544155415641574883ec204189cc440fb6ea488b0da3924a01e86e8508004885c0746c488b80880000004885c07460488b70304885f6745731ff3b7e187d50488b5cfe20ffc74885db74ef4531f6443b73187de64a8b4cf32041ffc64885c974ed4585e47406443b611475e24989cf31d2e8f6373a0084c075d44584ed750a4180bfe80000000075c5418b4710eb0231c04883c420415f415e415d415c5f5e5bc3")
WEAKEST = bytes.fromhex("5356574154415541564157554883ec384189cc440fb6ea48c74424200000000048bdffffffffffffff7f488b0d8f924a01e85a8508004885c00f8437010000488b80880000004885c00f8427010000488b70304885f60f841a01000031ff3b7e180f8d0f010000488b5cfe20ffc74885db74eb4531f6443b73187de24a8b4cf32041ffc64885c974ed4585e47406443b611475e24989cf31d2e8d2373a0084c075d44584ed750a4180bfe80000000075c54c89f931d24531c0e832273a004863c04889442428418b4f10e8019d71004863c0480faf4424284889442428c7442430640000004c89f9ba080000004531c0e8fb263a003b4424307d04894424304c89f9ba090000004531c0e8e1263a003b4424307d04894424304c89f9ba0a0000004531c0e8c7263a003b4424307d04894424308b44243083f80a7d05b80a0000004863c8488b442428486bc064489948f7f94889442428488b4424284839e80f8d11ffffff4889c5418b47104889442420e900ffffff488b4424204883c4385d415f415e415d415c5f5e5bc3")
OLD_X2 = bytes.fromhex("5356574154415541564157554883ec384189cc440fb6ea48c74424200000000048bdffffffffffffff7f488b0d8f924a01e85a8508004885c00f8403010000488b80880000004885c00f84f3000000488b70304885f60f84e600000031ff3b7e180f8ddb000000488b5cfe20ffc74885db74eb4531f6443b73187de24a8b4cf32041ffc64885c974ed4585e47406443b611475e24989cf31d2e8d2373a0084c075d44584ed750a4180bfe80000000075c54c89f931d24531c0e832273a004863c04889442428418b4f10e8019d71004863c0480faf44242848894424284c89f9ba080000004531c0e803273a0083f8647c2c4c89f9ba090000004531c0e8ee263a0083f8647c174c89f9ba0a0000004531c0e8d9263a0083f8647c02eb0548d1642428488b4424284839e80f8d45ffffff4889c5418b47104889442420e934ffffff488b4424204883c4385d415f415e415d415c5f5e5bc3")   # previous weakest build (flat x2 resist); accepted so it can be replaced
OLD_BROKEN = bytes.fromhex("53565741544155415641574883ec204189cc440fb6ea488b0da3924e01e86e8508004885c0746c488b80880000004885c07460488b70304885f6745731ff3b7e187d50488b5cfe20ffc74885db74ef4531f6443b73187de64a8b4cf32041ffc64885c974ed4585e47406443b611475e24989cf31d2e8f6373a0084c075d44584ed750a4180bfe80000000075c5418b4710eb0231c04883c420415f415e415d415c5f5e5bc3")   # earlier crashing test build; accepted so it can be replaced
CALL_OFF  = 0xb82469
CALL_ORIG = bytes.fromhex("e8a2564d01")
CALL_NEW  = bytes.fromhex("e872cadb00")
def main():
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    path = a[0]; opts = a[1:]
    revert = "--revert" in opts
    mode = "leftmost" if "leftmost" in opts else "weakest"
    d = bytearray(open(path, "rb").read())
    cave = bytes(d[CAVE_OFF:CAVE_OFF+CAVE_LEN]); call = bytes(d[CALL_OFF:CALL_OFF+5])
    known = [ORIG, LEFTMOST + ORIG[len(LEFTMOST):], WEAKEST, OLD_X2 + ORIG[len(OLD_X2):], OLD_BROKEN + ORIG[len(OLD_BROKEN):]]
    if cave not in known or call not in (CALL_ORIG, CALL_NEW):
        sys.exit("This does not look like the expected GameAssembly.dll (game version differs?). Nothing changed.")
    bak = path + ".autobattle.bak"
    if revert:
        d[CAVE_OFF:CAVE_OFF+CAVE_LEN] = ORIG; d[CALL_OFF:CALL_OFF+5] = CALL_ORIG
        open(path, "wb").write(d); print("Reverted auto-battle targeting."); return
    if not os.path.exists(bak): shutil.copyfile(path, bak)
    new = WEAKEST if mode == "weakest" else LEFTMOST + ORIG[len(LEFTMOST):]
    d[CAVE_OFF:CAVE_OFF+CAVE_LEN] = new; d[CALL_OFF:CALL_OFF+5] = CALL_NEW
    open(path, "wb").write(d); print("Patched: auto-battle mode =", mode, "| backup:", bak)
main()
