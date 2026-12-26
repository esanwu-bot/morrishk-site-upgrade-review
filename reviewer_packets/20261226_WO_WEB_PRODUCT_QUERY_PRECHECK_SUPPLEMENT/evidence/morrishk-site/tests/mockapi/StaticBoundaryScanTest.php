<?php

namespace tests\mockapi;

use Codeception\Test\Unit;

/**
 * 静态越界扫描：生产代码无真实 Client / TokenProvider / Guzzle / 数据库引用，
 * 前端 "use client" 组件不导入服务端 client.ts，不引用上游 DTO/Token 字段。
 */
class StaticBoundaryScanTest extends Unit
{
    private function root(): string
    {
        return dirname(__DIR__, 2);
    }

    private function collectFiles(string $dir, array $extensions = ['php']): array
    {
        $out = [];
        if (!is_dir($dir)) {
            return $out;
        }
        $it = new \RecursiveIteratorIterator(new \RecursiveDirectoryIterator($dir, \FilesystemIterator::SKIP_DOTS));
        foreach ($it as $file) {
            if ($file->isFile() && in_array(strtolower($file->getExtension()), $extensions, true)) {
                $out[] = $file->getPathname();
            }
        }
        return $out;
    }

    private function phpCodeOnly(string $src): string
    {
        $code = '';
        foreach (token_get_all($src) as $token) {
            if (is_array($token)) {
                if ($token[0] === T_COMMENT || $token[0] === T_DOC_COMMENT) {
                    continue;
                }
                $code .= $token[1];
            } else {
                $code .= $token;
            }
        }
        return $code;
    }

    public function testNewBackendProductionPhpHasNoRealClientTokenOrHttpCalls(): void
    {
        $r = $this->root();
        $paths = [
            $r . '/service/products', $r . '/service/dsbit', $r . '/components/api',
            $r . '/controllers/api', $r . '/web/api', $r . '/config/api.php', $r . '/config/api-test.php',
        ];
        $forbidden = [
            'DsBitProductApiClient', 'ClientCredentialsTokenProvider', 'TokenProvider',
            'GuzzleHttp', 'curl_exec(', 'fsockopen(', 'stream_socket_client(',
        ];
        foreach ($paths as $p) {
            $files = is_file($p) ? [$p] : $this->collectFiles($p);
            $this->assertNotEmpty($files);
            foreach ($files as $file) {
                $content = $this->phpCodeOnly(file_get_contents($file));
                foreach ($forbidden as $needle) {
                    $this->assertStringNotContainsString($needle, $content, "Forbidden token '$needle' in $file");
                }
            }
        }

        // api.php / api-test.php 不加载旧 web.php / params.php / db.php，不注册 db 或 mailer 配置键
        foreach (['config/api.php', 'config/api-test.php'] as $cfgRel) {
            $c = $this->phpCodeOnly(file_get_contents($r . '/' . $cfgRel));
            $this->assertStringNotContainsString("db.php", $c);
            $this->assertStringNotContainsString("config/web.php", $c);
            $this->assertStringNotContainsString("params['UrlRules']", $c);
            $this->assertStringNotContainsString("'db' =>", $c);
            $this->assertStringNotContainsString("'mailer' =>", $c);
            $this->assertStringNotContainsString('gii', $c);
        }
    }

    public function testFakeProviderLivesOnlyInTestsAndImplementsPort(): void
    {
        $r = $this->root();
        $fakeFile = $r . '/tests/fake/FakeDsBitProductProvider.php';
        $this->assertFileExists($fakeFile);
        $this->assertFileNotExists($r . '/service/dsbit/FakeDsBitProductProvider.php');

        $prodDsbitFiles = $this->collectFiles($r . '/service/dsbit');
        $names = array_map('basename', $prodDsbitFiles);
        sort($names);
        $this->assertSame(['DisabledDsBitProductProvider.php', 'DsBitProductProvider.php'], $names);
    }

    public function testFrontendComponentsOnlyDependOnMorrishkTypesAndServerOnlyAdapterRule(): void
    {
        $r = $this->root();
        $fe = $r . '/frontend/src';
        $files = array_merge(
            $this->collectFiles($fe . '/components', ['ts', 'tsx']),
            $this->collectFiles($fe . '/app', ['ts', 'tsx'])
        );
        $this->assertNotEmpty($files);

        foreach ($files as $file) {
            $content = file_get_contents($file);
            if (strpos($content, '"use client"') !== false || strpos($content, "'use client'") !== false) {
                $this->assertStringNotContainsString('lib/api/client', $content, '"use client" file imports server client.ts: ' . $file);
            }
            foreach (['document_id', 'DsBitProductClient', 'DsBitProductApiClient', 'Bearer ', 'TokenProvider', 'NEXT_PUBLIC_API'] as $bad) {
                $this->assertStringNotContainsString($bad, $content, "Frontend UI file $file contains forbidden reference $bad");
            }
        }

        // client.ts 不把 API_BASE_URL 暴露为 NEXT_PUBLIC_*（去除 JS 注释后检查代码本体）
        $clientTs = file_get_contents($fe . '/lib/api/client.ts');
        $clientCode = preg_replace('#/\*[\s\S]*?\*/|//[^\r\n]*#', '', $clientTs);
        $this->assertStringNotContainsString('NEXT_PUBLIC_', $clientCode);
    }

    public function testPackageManagerAndDependencyManifestPinned(): void
    {
        $pkg = json_decode(file_get_contents($this->root() . '/frontend/package.json'), true);
        $this->assertSame('pnpm@9.12.0', $pkg['packageManager']);
        $this->assertArrayNotHasKey('playwright', $pkg['devDependencies']);
        $this->assertArrayNotHasKey('@testing-library/react', $pkg['devDependencies']);
        $this->assertSame('next build', $pkg['scripts']['build'], '不得为绕过沙箱限制擅改 package.json build 脚本');
    }
}
